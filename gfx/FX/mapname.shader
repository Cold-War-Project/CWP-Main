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

	# CWP: the flat map is only asked for its size, the switch of the war room theme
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
		// is wider for its height than all others (8192 x 3520, theirs 8192 x 3616 or 3624). Asking for the
		// size reads no texture, and all other themes skip every branch marked CWP. The game itself never
		// uses the flat map here: should it not supply it, the size is 0, and names are light with a dark
		// edge in every theme, because they can be read on both maps and black ones can't.
		bool CwpWarRoom()
		{
			float2 Size;
			PdxTex2DSize( FlatmapTexture, Size );
			return Size.x > 2.3f * Size.y || Size.y < 1.0f;
		}

		// CWP: names on the black board are lamp light with a thin dark edge, a second and wider cut
		// through the same distance field. Ddx and Ddy are the slopes of UV, Ratio is CalcTexelPixelRatio().
		void CwpName( float2 UV, float2 Ddx, float2 Ddy, float Ratio, inout float3 Color, inout float Alpha )
		{
			float Sample = PdxTex2DGradUpscaleNative( FontAtlas, UV, Ddx, Ddy ).r;
			float HalfRange = 0.0025f + Ratio * LodFactor * 0.5f;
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

				bool WarRoom = CwpWarRoom(); // CWP
				if ( !WarRoom ) { // CWP: lamp light gets no fog
				// Fog of war
				Color = ApplyFogOfWar( Color, Input.WorldSpacePos );
				} // CWP

				// Flatmap color
				Color = lerp( Color, FlatmapColor, _FlatmapLerp);

				float2 NameDdx = ddx( Input.TexCoord ); // CWP
				float2 NameDdy = ddy( Input.TexCoord ); // CWP
				float NameRatio = CalcTexelPixelRatio( Input.TexCoord * TextureSize ); // CWP
				if ( WarRoom ) { CwpName( Input.TexCoord, NameDdx, NameDdy, NameRatio, Color, Alpha ); } // CWP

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

