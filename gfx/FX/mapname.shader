Includes = {
	"sharedconstants.fxh"
	"jomini/countrynames.fxh"
	"distance_fog.fxh"
	"fog_of_war.fxh"
}

VertexShader =
{
	MainCode MapNameVertexShader
	{
		Input = "VS_INPUT_MAPNAME"
		Output = "VS_OUTPUT_MAPNAME"
		Code
		[[
			PDX_MAIN
			{
				VS_OUTPUT_MAPNAME Out = MapNameVertexShader( Input, _FlatmapHeight, _FlatmapLerp );
				return Out;
			}
		]]
	}
}

PixelShader =
{
	TextureSampler FontAtlas
	{
		Ref = PdxTexture0
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Clamp"
		SampleModeV = "Clamp"
	}

	# CWP: the flat map is only read for the switch of the war room theme
	TextureSampler FlatmapTexture
	{
		Ref = Flatmap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Clamp"
	}

	Code
	[[
		// CWP: the switch of the war room theme. Its flat map (gfx/map/textures/cwp_war_room/cwp_board.dds)
		// has a pure green square of 64 pixels in the bottom left corner, where other flat maps show water.
		// Returns 1 for our theme and 0 for all others: they never enter a branch marked CWP.
		float CwpWarRoom()
		{
			float3 Flag = PdxTex2DLod0( FlatmapTexture, float2( 32.0f / 8192.0f, 1.0f - 32.0f / 3616.0f ) ).rgb;
			return step( 0.9f, Flag.g ) * step( Flag.r, 0.1f ) * step( Flag.b, 0.1f );
		}

		// CWP: names on the black board are lamp light with a thin dark edge, a second and wider cut
		// through the same distance field.
		void CwpName( float2 UV, inout float3 Color, inout float Alpha )
		{
			float Sample = PdxTex2DUpscaleNative( FontAtlas, UV ).r;
			float HalfRange = 0.0025f + CalcTexelPixelRatio( UV * TextureSize ) * LodFactor * 0.5f;
			float Mid = 0.5f - ThicknessBias;
			float Edge = smoothstep( max( 0.02f, Mid - 5.0f * HalfRange ), max( 0.03f, Mid - HalfRange ), Sample ) * Transparency * 0.6f;

			float Total = Alpha + Edge * ( 1.0f - Alpha );
			Color = float3( 0.85f, 0.80f, 0.71f ) * Alpha / max( Total, 0.001f );
			Alpha = Total;
		}
	]]

	MainCode MapNamePixelShader
	{
		Input = "VS_OUTPUT_MAPNAME"
		Output = "PDX_COLOR"
		Code
		[[
			PDX_MAIN
			{
				float Alpha = CalcAlphaDistanceField( FontAtlas, Input.TexCoord );

				float DayNightModifier = smoothstep( 0.3, 0.35, _DayNightValue );
				float3 Color = lerp( vec3( 0.0 ), vec3( 0.75 ), DayNightModifier * ( 1.0 - _FlatmapLerp ) );
				float3 FlatmapColor = Color; // Pre effects color

				// Fog of war
				Color = ApplyFogOfWar( Color, Input.WorldSpacePos );

				// Flatmap color
				Color = lerp( Color, FlatmapColor, _FlatmapLerp);

				if ( CwpWarRoom() > 0.5f ) { CwpName( Input.TexCoord, Color, Alpha ); } // CWP

				return float4( Color, Alpha );
			}
		]]
	}
}


BlendState BlendState
{
	BlendEnable = yes
	SourceBlend = "src_alpha"
	DestBlend = "inv_src_alpha"
	WriteMask = "RED|GREEN|BLUE"
}

RasterizerState RasterizerState
{
	frontccw = yes
}

DepthStencilState DepthStencilState
{
	DepthEnable = no
}


Effect mapname
{
	VertexShader = "MapNameVertexShader"
	PixelShader = "MapNamePixelShader"
}

